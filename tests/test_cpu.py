import importlib.util
from pathlib import Path
import sys, types
import torch
spec=importlib.util.spec_from_file_location('scene_nodes', Path(__file__).resolve().parents[1]/'scene_nodes.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
assert m.parse_scenes('5 | Pond\n5 | Reeds')==[(124,'Pond'),(124,'Reeds')]
assert len(m.parse_scenes(m.DEFAULT_SCENES))==2
for bad in ('','0 | x','16 | x','4 | '):
    try:m.parse_scenes(bad)
    except ValueError:pass
    else:raise AssertionError(bad)
a=torch.zeros(24,8,8,3); b=torch.ones_like(a)
au={'waveform':torch.ones(1,1,24000),'sample_rate':24000}
tail=m.H3SceneTail().extract(a,au,6)
assert tail[0].shape[0]==1 and tail[1].shape[0]==6 and tail[2]['waveform'].shape[-1]==6000
for n in (0,4):
    v,s=m.H3SceneJoin().join(a,au,b,au,n)
    assert v.shape[0]==48-n and s['waveform'].shape[-1]==(48-n)*1000
class Node:
    def __init__(self,id):self.id=id
    def out(self,i):return [self.id,i]
class Builder:
    def __init__(self):self.graph={}
    def node(self,t,id,**kw):self.graph[id]={'class_type':t,'inputs':kw};return Node(id)
    def finalize(self):return self.graph
sys.modules['comfy_execution']=types.ModuleType('comfy_execution')
g=types.ModuleType('comfy_execution.graph_utils');g.GraphBuilder=Builder;sys.modules[g.__name__]=g
n=types.ModuleType('nodes');n.NODE_CLASS_MAPPINGS={k:object for k in ['CodecOPSDRef2VAEncode','SelfLiftH3Sampler','KSamplerSelect','BasicScheduler','ConditioningZeroOut','VAEDecode','VAEDecodeAudio','LongForgeH3RefModApply']};sys.modules['nodes']=n
for mode,key in [('last_frame','ref_images.ref_image_0'),('tail_video_audio','ref_videos.ref_video_0'),('none',None)]:
    x=m.H3SceneProject().build(['m',0],['c',0],['v',0],['a',0],m.DEFAULT_SCENES,768,448,6,4,0.4,1,201,mode,22,0,m.DEFAULT_UPSCALER)
    assert x['result']==(['scene_2_join',0],['scene_2_join',1]); gr=x['expand']
    assert all(not k.startswith('ref_') for k in gr['scene_1_encode']['inputs'])
    assert gr['scene_2_selflift']['inputs']['transition_step']==4 and gr['schedule']['inputs']['steps']==6
    if key:assert key in gr['scene_2_encode']['inputs']
    else:assert 'scene_2_context' not in gr
print('PASS: parsing, synthetic AV join, and mock graph expansion')

# New studio modes use the same SelfLift chain; selecting scene 2 keeps scene 1 context.
assert m.parse_scenes('[{"name":"Intro","prompt":"Pond"}]') == [(124,'Pond')]
scenes='[{"name":"Intro","seconds":2,"prompt":"Pond"},{"name":"Middle","seconds":3,"prompt":"Reeds"},{"name":"End","seconds":4,"prompt":"Sunset"}]'
args=(['m',0],['c',0],['v',0],['a',0],scenes,768,448,6,4,0.4,1,201,'last_frame',22,0,m.DEFAULT_UPSCALER)
for mode,selected,expected in [('ALL SCENES',2,'scene_3_join'),('THROUGH SELECTED',2,'scene_2_join'),('SELECTED CLIP',2,'scene_2_video')]:
    result=m.H3SceneProject().build(*args,project_name='Test',run_mode=mode,selected_scene=selected)
    gr=result['expand']
    assert result['result'][0][0]==expected
    assert ('scene_3_selflift' in gr)==(mode=='ALL SCENES')
    assert gr['scene_2_context']['inputs']['images']==['scene_1_video',0]
    assert gr['scene_2_selflift']['inputs']['seed']==202
    if mode=='SELECTED CLIP':
        assert result['result'][1]==['scene_2_audio',0] and 'scene_2_join' not in gr
for mode,selected in [('INVALID',1),('SELECTED CLIP',4)]:
    try: m.H3SceneProject().build(*args,run_mode=mode,selected_scene=selected)
    except ValueError: pass
    else: raise AssertionError((mode,selected))
print('PASS: studio run modes, legacy JSON, selected-scene context and validation')

# RefMod graph uses the native registered LongForge node for each scene.
result=m.H3SceneProject().build(*args,mods=['refmod_loader',0])
for i in range(1,4):
    entry=result['expand'][f'scene_{i}_mods']
    assert entry['class_type']=='LongForgeH3RefModApply'
    assert entry['inputs']['mods']==['refmod_loader',0]
    assert type(entry['inputs']['scramble_keep']) is int
    assert result['expand'][f'scene_{i}_selflift']['inputs']['positive']==[f'scene_{i}_mods',0]
# No loader connection means no RefMod Apply dependency.
del n.NODE_CLASS_MAPPINGS['LongForgeH3RefModApply']
assert 'scene_1_mods' not in m.H3SceneProject().build(*args)['expand']
try: m.H3SceneProject().build(*args,mods=['refmod_loader',0])
except RuntimeError as e: assert 'LongForge' in str(e)
else: raise AssertionError('Missing Apply node was not detected')
print('PASS: RefMod routing and missing-dependency guard')
