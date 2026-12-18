"""Built-in sample asset metadata from the bonus specification."""

SAMPLE_ASSETS = [
    {"name": "SM_Chair_01", "category": "Meshes", "path": "/Game/Props/SM_Chair_01", "size_kb": 420, "referencers": ["/Game/Maps/Ballroom"]},
    {"name": "T_Velvet_Red", "category": "Textures", "path": "/Game/Materials/T_Velvet_Red", "size_kb": 8100, "referencers": ["/Game/Materials/M_Curtain"]},
    {"name": "M_Curtain", "category": "Materials", "path": "/Game/Materials/M_Curtain", "size_kb": 60, "referencers": ["/Game/Props/SM_Curtain"]},
    {"name": "SK_Gown_Lady", "category": "Meshes", "path": "/Game/Characters/Costume/SK_Gown_Lady", "size_kb": 15300, "referencers": []},
    {"name": "T_Gown_Diffuse", "category": "Textures", "path": "/Game/Characters/Costume/T_Gown_Diffuse", "size_kb": 10240, "referencers": ["/Game/Characters/Costume/SK_Gown_Lady"]},
    {"name": "SM_Candelabra", "category": "Meshes", "path": "/Game/Set/SM_Candelabra", "size_kb": 530, "referencers": ["/Game/Maps/Ballroom"]},
]
