import maya.cmds as cmds

from Pyside6 import QtWidgets, QtCore

# Select Meshes:
#   Distinguish between valid and non-valid objects (AKA the program should reject anything that doesn't have a mesh property)
def get_selected_meshes():
    selection = cmds.ls(selection=True, long=True, objectsOnly=True) or []

    meshes = []

# Once selected, the tool should be able to:
#   Project UVs
#   Unfold UVs
#   Layout UVs

# Additionally, to check UV quality, the tool should have a way to turn on:
#   Checker texture
#   Stretched UVs ?
#   Overlapping/ reversed UVs ? 


# All of this will be controlled through a controller
    # Controllr Function

# And then shown using PySide
    # GUI Function