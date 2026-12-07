import maya.cmds as cmds

from PySide6 import QtWidgets, QtCore

# Select Meshes:
#   Distinguish between valid and non-valid objects (AKA the program should reject anything that doesn't have a mesh property)


def get_selected_meshes():

    # Get current Maya selection
    selection = cmds.ls(selection=True, long=True, objectsOnly=True) or []

    # Create empty list for VALID meshes
    meshes = []

    # For each selected obj:
    for obj in selection:
        node_type = cmds.nodeType(obj)

        # If obj is a transform:
        if node_type == "transform":
            # Find its child shape nodes
            shapes = cmds.listRelatives(obj, shapes=True, noIntermediate=True, fullPath=True) or []

            # For each shape:
            for shape in shapes:
                # If shape is a polygon mesh:
                if cmds.nodeType(shape) == "mesh":
                # Add parent transform to list
                    meshes.append (obj)
                    break

        # Else if obj a is mesh shape:
        elif node_type == "mesh":
            # Find parent transform & add to list
            parents = cmds.listRelatives(obj, parent=True, fullPath=True) or []

            if parents:
                meshes.append(parents[0])

    # Remove duplicates
    meshes = list(dict.fromkeys(meshes))

    # Return results
    return meshes

# Once selected, the tool should be able to:
    # Project UVs
def project_uvs(mesh):
    cmds.polyAutoProjection(mesh + ".f[*]", planes=6, optimize=0, layout=0, scaleMode=0, constructionHistory=False)

    # Unfold UVs
def unfold_uvs(mesh):
    cmds.unfold(mesh + ".map[*]", iterations=500, stoppingThreshold=0.001)

    # Layout UVs
def layout_uvs(mesh):
    cmds.polyLayoutUV(mesh + ".f[*]", layout=1)

# Additionally, to check UV quality, the tool should have a way to turn on:
    # Checker texture
def show_checker():
    # UV Editor
    editor = "polyTexturePlacementPanel1"

    # Toggle Checker Map
    current_state = cmds.textureWindow(editor, query=True, displayCheckered=True)
    cmds.textureWindow(editor, edit=True, displayCheckered=not current_state)

    # Stretched UVs ?
def show_distortion():
    editor = "polyTexturePlacementPanel1"

    current_state = cmds.textureWindow(editor, query=True, displayDistortion=True)
    cmds.textureWindow(editor, edit=True, displayDistortion=not current_state)


def run_selection():
    meshes = get_selected_meshes()

    if not meshes:
        cmds.warning("Please select a mesh")
        return

    run_uv_assistant(meshes)

# All of this will be controlled through a controller
    # Controllr Function
def run_uv_assistant(meshes):

    for mesh in meshes:
        project_uvs(mesh)
        unfold_uvs(mesh)
        layout_uvs(mesh)

# And then shown using PySide

    # GUI Function
class UVAssistant(QtWidgets.QDialog):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.setWindowTitle("UV Assistant")
        self.setMinimumWidth(320)

        self.create_ui()
        self.connect_signals()

    def create_ui(self):
        self.main_layout = QtWidgets.QVBoxLayout(self)

        self.checker_button = QtWidgets.QPushButton("Checker Texture")
        self.distortion_button = QtWidgets.QPushButton("Check UV Distortion")
        self.shaded_button = QtWidgets.QPushButton("Check Shaded UVs")

        self.main_layout.addWidget(self.checker_button)
        self.main_layout.addWidget(self.distortion_button)
        self.main_layout.addWidget(self.shaded_button)

        self.linebreak_label = QtWidgets.QLabel("")

        self.generate_button = QtWidgets.QPushButton("GENERATE UVs")

        self.main_layout.addWidget(self.linebreak_label)
        self.main_layout.addWidget(self.generate_button)

    def connect_signals(self):
        self.generate_button.clicked.connect(run_selection)
        self.checker_button.clicked.connect(show_checker)
        self.distortion_button.clicked.connect(show_distortion)


def show_ui():
    global uv_assistant_window

    uv_assistant_window = UVAssistant()
    uv_assistant_window.show()