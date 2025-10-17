# GitHub Copilot Chat Blender Add-on
# This add-on integrates GitHub Copilot Chat into Blender for generating 3D assets and scripts.

bl_info = {
    "name": "Copilot Chat",
    "author": "AI Assistant",
    "version": (1, 0),
    "blender": (3, 0, 0),
    "location": "View3D > Sidebar > Copilot",
    "description": "Integrate GitHub Copilot Chat for asset and script generation",
    "category": "Development",
}

import bpy
from bpy.types import Panel, Operator, PropertyGroup
from bpy.props import StringProperty, BoolProperty, IntProperty

# Import modules
from . import oauth, api_client, chat_store
from analyzer import is_safe
from execution import approve_and_execute

class CopilotChatProperties(PropertyGroup):
    prompt: StringProperty(name="Prompt", default="")
    preview_mode: BoolProperty(name="Preview Only", default=True)
    execute_approved: BoolProperty(name="Execute Approved", default=False)
    auth_token: StringProperty(name="Auth Token", default="")
    usage_count: IntProperty(name="API Usage", default=0)

class CopilotChatPanel(Panel):
    bl_label = "Copilot Chat"
    bl_idname = "VIEW3D_PT_copilot_chat"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Copilot'

    def draw(self, context):
        layout = self.layout
        props = context.scene.copilot_props

        # Auth section
        box = layout.box()
        box.label(text="Authentication")
        if not oauth.get_token():
            box.operator("copilot.authenticate")
        else:
            box.label(text="Authenticated")
            box.operator("copilot.logout")

        # Chat section
        box = layout.box()
        box.label(text="Chat")
        box.prop(props, "prompt")
        box.operator("copilot.send_prompt")

        # History
        box = layout.box()
        box.label(text="History")
        history = chat_store.get_history()
        for i, msg in enumerate(history[-5:]):  # Last 5
            box.label(text=f"{i+1}: {msg['prompt'][:20]}...")
        # Placeholder for search

        # Settings
        box = layout.box()
        box.label(text="Settings")
        box.prop(props, "preview_mode")
        box.prop(props, "execute_approved")
        box.label(text=f"Usage: {api_client.get_usage()}")

class CopilotAuthenticateOperator(Operator):
    bl_idname = "copilot.authenticate"
    bl_label = "Authenticate with GitHub"

    def execute(self, context):
        try:
            token = oauth.authenticate()
            api_client.set_token(token)
            self.report({'INFO'}, "Authenticated successfully")
        except Exception as e:
            self.report({'ERROR'}, f"Authentication failed: {str(e)}")
        return {'FINISHED'}

class CopilotLogoutOperator(Operator):
    bl_idname = "copilot.logout"
    bl_label = "Logout"

    def execute(self, context):
        oauth.logout()
        api_client.set_token(None)
        self.report({'INFO'}, "Logged out")
        return {'FINISHED'}

class CopilotSendPromptOperator(Operator):
    bl_idname = "copilot.send_prompt"
    bl_label = "Send Prompt"

    def execute(self, context):
        props = context.scene.copilot_props
        prompt = props.prompt
        if not prompt:
            self.report({'WARNING'}, "No prompt entered")
            return {'CANCELLED'}
        try:
            response = api_client.send_prompt(prompt, context)
            api_client.increment_usage()
            chat_store.add_message(prompt, response)
            # Handle script
            if 'suggested_script' in response and props.execute_approved:
                code = response['suggested_script']['code']
                safe, warnings = is_safe(code)
                if safe:
                    success, msg = approve_and_execute(code, context)
                    if success:
                        self.report({'INFO'}, f"Script executed: {msg}")
                    else:
                        self.report({'ERROR'}, f"Execution failed: {msg}")
                else:
                    self.report({'WARNING'}, f"Script not safe: {warnings}")
            # Display response
            self.report({'INFO'}, f"Response: {response['messages'][0]['content']}")
        except Exception as e:
            self.report({'ERROR'}, f"Failed to send prompt: {str(e)}")
        return {'FINISHED'}

def register():
    bpy.utils.register_class(CopilotChatProperties)
    bpy.utils.register_class(CopilotChatPanel)
    bpy.utils.register_class(CopilotAuthenticateOperator)
    bpy.utils.register_class(CopilotLogoutOperator)
    bpy.utils.register_class(CopilotSendPromptOperator)
    bpy.types.Scene.copilot_props = bpy.props.PointerProperty(type=CopilotChatProperties)
    
    # Load saved token on startup
    saved_token = oauth.get_token()
    if saved_token:
        api_client.set_token(saved_token)

def unregister():
    bpy.utils.unregister_class(CopilotSendPromptOperator)
    bpy.utils.unregister_class(CopilotLogoutOperator)
    bpy.utils.unregister_class(CopilotAuthenticateOperator)
    bpy.utils.unregister_class(CopilotChatPanel)
    bpy.utils.unregister_class(CopilotChatProperties)
    del bpy.types.Scene.copilot_props

if __name__ == "__main__":
    register()