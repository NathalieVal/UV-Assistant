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
    cmds.polyAutoProjection(mesh + ".f[*]", planes=6, optimize=0, layout=0, scaleMode=0)

    # Unfold UVs
def unfold_uvs(mesh):
    cmds.unfold(mesh + ".map[*]", iterations=500, stoppingThreshold=0.001)

    # Layout UVs
def layout_uvs(mesh, padding=1.0, layout_mode=2, rotation_mode=1, scale_mode=1):
    cmds.polyLayoutUV(mesh + ".f[*]", layout=layout_mode, percentageSpace=padding, rotateForBestFit=rotation_mode, scale=scale_mode)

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


def run_selection(padding=1.0, layout_mode=2, rotation_mode=1, scale_mode=1):
    meshes = get_selected_meshes()

    if not meshes:
        cmds.warning("Please select a mesh")
        return

    run_uv_assistant(meshes, padding, layout_mode, rotation_mode, scale_mode)

# All of this will be controlled through a controller
    # Controllr Function
def run_uv_assistant(meshes, padding=0.02, layout_mode=2, rotation_mode=1, scale_mode=1):

    for mesh in meshes:
        project_uvs(mesh)
        unfold_uvs(mesh)
        layout_uvs(mesh, padding, layout_mode, rotation_mode, scale_mode)

# And then shown using PySide

    # GUI Function
class UVAssistant(QtWidgets.QDialog):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.setWindowTitle("UV Assistant")
        self.setMinimumWidth(320)

        self.create_ui()
        self.connect_signals()
        self.selection_job = cmds.scriptJob(event=["SelectionChanged", self.update_selection_count])

        self.update_selection_count()

    def update_selection_count(self):
        meshes = get_selected_meshes()

        self.selection_label.setText(f"Selected Meshes: {len(meshes)}")

    def closeEvent(self, event):
        if cmds.scriptJob(exists=self.selection_job):
            cmds.scriptJob(kill=self.selection_job, force=True)

        super().closeEvent(event)

    def create_ui(self):
        self.main_layout = QtWidgets.QVBoxLayout(self)

        self.checker_button = QtWidgets.QPushButton("Checker Texture")
        self.distortion_button = QtWidgets.QPushButton("Check UV Distortion")
        self.shaded_button = QtWidgets.QPushButton("Check Shaded UVs")

        self.main_layout.addWidget(self.checker_button)
        self.main_layout.addWidget(self.distortion_button)

        self.linebreak_label = QtWidgets.QLabel("")

        self.selection_label = QtWidgets.QLabel("selected Meshes: 0")


        self.padding_label = QtWidgets.QLabel("UV Shell Padding")

        self.padding_slider = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        self.padding_slider.setRange(0, 500)
        self.padding_slider.setValue(100)

        self.padding_input = QtWidgets.QDoubleSpinBox()
        self.padding_input.setRange(0.0, 5.0)
        self.padding_input.setSingleStep(0.01)
        self.padding_input.setDecimals(1)
        self.padding_input.setValue(1.0)

        self.main_layout.addWidget(self.padding_label)
        self.main_layout.addWidget(self.padding_slider)
        self.main_layout.addWidget(self.padding_input)

        self.layout_label = QtWidgets.QLabel("Layout Mode")
        self.layout_combo = QtWidgets.QComboBox()

        self.layout_combo.addItem("Square (0–1)", 2)
        self.layout_combo.addItem("Along U", 1)

        self.rotation_label = QtWidgets.QLabel("Shell Rotation")
        self.rotation_combo = QtWidgets.QComboBox()

        self.rotation_combo.addItem("No Rotation", 0)
        self.rotation_combo.addItem("90 Degrees", 1)
        self.rotation_combo.addItem("Free Rotation", 2)

        self.scale_label = QtWidgets.QLabel("Shell Scaling")
        self.scale_combo = QtWidgets.QComboBox()

        self.scale_combo.addItem("No Scaling", 0)
        self.scale_combo.addItem("Uniform", 1)
        self.scale_combo.addItem("Non-Proportional", 2)

        self.main_layout.addWidget(self.layout_label)
        self.main_layout.addWidget(self.layout_combo)

        self.main_layout.addWidget(self.rotation_label)
        self.main_layout.addWidget(self.rotation_combo)

        self.main_layout.addWidget(self.scale_label)
        self.main_layout.addWidget(self.scale_combo)


        self.generate_button = QtWidgets.QPushButton("GENERATE UVs")

        self.main_layout.addWidget(self.linebreak_label)
        self.main_layout.addWidget(self.selection_label)
        self.main_layout.addWidget(self.generate_button)

    def connect_signals(self):
        self.generate_button.clicked.connect(lambda checked=False: run_selection(self.padding_input.value(), self.layout_combo.currentData(), self.rotation_combo.currentData(), self.scale_combo.currentData()))

        self.padding_slider.valueChanged.connect(lambda value: self.padding_input.setValue(value / 1000))

        self.padding_input.valueChanged.connect(lambda value: self.padding_slider.setValue(round(value * 1000)))

        self.checker_button.clicked.connect(show_checker)
        self.distortion_button.clicked.connect(show_distortion)


def show_ui():
    global uv_assistant_window

    uv_assistant_window = UVAssistant()
    uv_assistant_window.show()
