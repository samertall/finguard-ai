"""Opt-in live AgentCore harness client; preserves deployed instructions."""
import os, uuid, json

def invoke(prompt):
    if os.environ.get('FINGUARD_APPROVE_AWS_USAGE') != 'YES':
        raise RuntimeError('AWS invocation disabled: explicit usage approval required')
    arn = os.environ['FINGUARD_HARNESS_ARN']
    import boto3
    from botocore.config import Config
    client = boto3.client('bedrock-agentcore', region_name=arn.split(':')[3], config=Config(retries={'total_max_attempts':1}, read_timeout=90))
    session = str(uuid.uuid4())
    res = client.invoke_harness(harnessArn=arn, qualifier='DEFAULT', runtimeSessionId=session,
        messages=[{'role':'user','content':[{'text':prompt}]}],
        allowedTools=[], maxIterations=10,maxTokens=2048,timeoutSeconds=60)
    text=[]; stop=None; usage=[]
    try:
        for event in res['stream']:
            for key in ('runtimeClientError','internalServerException','validationException','throttlingException','accessDeniedException'):
                if key in event: raise RuntimeError(f'{key}: {event[key]}')
            delta=event.get('contentBlockDelta',{}).get('delta',{})
            if 'text' in delta: text.append(delta['text'])
            if 'messageStop' in event: stop=event['messageStop'].get('stopReason')
            if 'metadata' in event: usage.append(event['metadata'])
    finally:
        res['stream'].close()
    if stop != 'end_turn': raise RuntimeError(f'Unexpected stop: {stop}')
    return {'response':''.join(text),'stop':stop,'usage':usage}

if __name__=='__main__':
    import sys
    print(json.dumps(invoke(' '.join(sys.argv[1:])), default=str,indent=2))
