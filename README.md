# Python Scripts for Importing Custom Datatypes and Material Instances into Marvel Rivals

This repository is a fork of peek6/Json2DA, with fixes and improved error handling to make the script more reliable for the modding community.

These scripts automate importing Unreal Engine assets, with the main focus being:

Creating custom material instances when modding by importing the JSON properties of the original MIs into a dummy parent material.

This fork is intended for Marvel Rivals modding (UE 5.3) and is based on the upstream fork’s tekken8 (UE 5.2, UE 5.3 compatible) branch, which is based on Tangerie's scripts for Hogwarts Legacy (UE 4.27chaos).

## Intended Workflow

1) In the Content Browser, create a dummy material with the same name as the in-game material instance.
   
2) Right-click on the new material and in the menu open 'Scripted Asset Actions', then select 'Import MI JSON 2 MM'.
   
3) Select the intended JSON file, confirm, and let the script run.
   
4) Right-click on the material and select 'Create Material Instance' from the menu.
   
5) Open the Material Instance and freely edit the textures, scalars, and vectors of your material.

## Install

1) Copy the contents of this repo into `[Project Name]/Content/Python/`.

2) Ensure the 'Python Editor Script Plugin' is enabled in Unreal Editor.

3) In Editor Preferences, search for Python and enable Developer Mode and Content Browser Integration.

4) Restart Unreal Editor.
