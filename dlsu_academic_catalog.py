"""DECEE manuscript presets, not an official registrar code list.
Sources: DLSU undergraduate degree programs and codes; graduate degree programs.
https://old.dlsu.edu.ph/colleges/gcoe/undergraduate-degree-programs/
https://old.dlsu.edu.ph/admissions/undergraduate/undergraduate-degree-codes/
https://old.dlsu.edu.ph/colleges/gcoe/graduate-degree-programs/
EES and CpE capitalization follow the requested departmental convention.
"""
GCOE = 'Gokongwei College of Engineering'
DECEE = 'Department of Electronics, Computer, and Electrical Engineering'
BS = 'Bachelor of Science'
LADDER = 'Bachelor and Master of Science'
MEP = 'Master of Engineering Program'
MS = 'Master of Science'
PHD = 'Doctor of Philosophy'
DEGREE_TYPES = [BS, LADDER, MEP, MS, PHD]
PROGRAMS = {
    'Electronics Engineering (ECE)': {
        BS: ('Electronics Engineering', 'BS-ECE'),
        LADDER: ('Electronics Engineering', 'BS-MS-ECE'),
        MEP: ('Electronics and Communications Engineering', 'MEP-ECE'),
        MS: ('Electronics and Communications Engineering', 'MS-ECE'),
        PHD: ('Electronics and Communications Engineering', 'PhD-ECE'),
    },
    'Computer Engineering (CpE)': {
        BS: ('Computer Engineering', 'BS-CpE'),
        LADDER: ('Computer Engineering', 'BS-MS-CpE'),
        MS: ('Computer Engineering', 'MS-CpE'),
        PHD: ('Computer Engineering', 'PhD-CpE'),
    },
    'Electrical Engineering (EES)': {
        BS: ('Electrical Engineering', 'BS-EES'),
    },
}

def infer_program(degree, abbreviation):
    name = degree.strip().lower()
    code = abbreviation.strip().lower()
    for program, presets in PROGRAMS.items():
        if any(name == title.lower() or code == abbr.lower()
               for title, abbr in presets.values()):
            return program
    if 'computer' in name or code.endswith('-cpe'):
        return 'Computer Engineering (CpE)'
    if 'electrical' in name or code.endswith(('-ees', '-ee')):
        return 'Electrical Engineering (EES)'
    return 'Electronics Engineering (ECE)'
