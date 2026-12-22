from .scene_nodes import H3SceneProject, H3SceneTail, H3SceneJoin

NODE_CLASS_MAPPINGS = {
    'H3SceneExtenderProject': H3SceneProject,
    'H3SceneExtenderTail': H3SceneTail,
    'H3SceneExtenderJoin': H3SceneJoin,
}
NODE_DISPLAY_NAME_MAPPINGS = {
    'H3SceneExtenderProject': 'H3 SelfLift · Project & Scenes',
    'H3SceneExtenderTail': 'H3 SelfLift · Previous Context',
    'H3SceneExtenderJoin': 'H3 SelfLift · Join AV',
}

WEB_DIRECTORY = './web'
__all__ = ['NODE_CLASS_MAPPINGS', 'NODE_DISPLAY_NAME_MAPPINGS', 'WEB_DIRECTORY']
