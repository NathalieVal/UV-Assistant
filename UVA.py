import maya.cmds as cmds

from Pyside6 import QtWidgets, QtCore

# Select Meshes:
#   Distinguish between valid and non-valid objects (AKA the program should reject anything that doesn't have a mesh property)
def get_selected_meshes():

    # Get current Maya selection
    selection = cmds.ls(selection=True, long=True, objectsOnly=True) or []

    # Create empty list for VALID meshes

    # For each selected obj:
        # If obj is a transform:
            # Find its child shape nodes

            # For each shape:
                # If shape is a polygon mesh:
                # Add parent transform to list

        # Else if obj a is mesh shape:
            # Find parent transform & add to list

    # Remove duplicates
    
    # Return results


# Once selected, the tool should be able to:
    # Project UVs
    # Unfold UVs
    # Layout UVs

# Additionally, to check UV quality, the tool should have a way to turn on:
    # Checker texture
    # Stretched UVs ?
    # Overlapping/ reversed UVs ? 


# All of this will be controlled through a controller
    # Controllr Function

# And then shown using PySide
    # GUI Function