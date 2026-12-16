"""Offline starter catalog. See CONFIGURATOR-V3.md for sources and limits.
Abbreviations are manuscript display labels, not guaranteed registrar codes.
"""
GCOE='Gokongwei College of Engineering'
DECEE='Department of Electronics, Computer, and Electrical Engineering'
CCS='College of Computer Studies'; CLA='College of Liberal Arts'; COS='College of Science'
COB='Ramon V. del Rosario College of Business'; CED='Br. Andrew Gonzalez FSC College of Education'
SOE='Carlos L. Tiu School of Economics'; LAW='Tañada-Diokno School of Law'; SOLL='School of Lifelong Learning'
DEPARTMENTS={
 GCOE:[DECEE,*['Department of '+x for x in ['Chemical Engineering','Civil Engineering','Industrial Engineering','Manufacturing Engineering and Management','Mechanical Engineering']]],
 CCS:['Department of '+x for x in ['Computer Technology','Information Technology','Software Technology']],
 CLA:['Department of '+x for x in ['Communication','Filipino','History','International Studies','Literature','Philosophy','Political Science and Development Studies','Psychology','Sociology and Behavioral Sciences','Theology and Religious Education']],
 COS:['Department of '+x for x in ['Biology','Chemistry','Mathematics and Statistics','Physics']],
 COB:['Department of '+x for x in ['Accountancy','Commercial Law','Decision Sciences and Innovation','Financial Management','Management and Organization','Marketing and Advertising']],
 CED:['Department of '+x for x in ['Counseling and Educational Psychology','Educational Leadership and Management','English and Applied Linguistics','Physical Education','Science Education']],
 SOE:['Department of Economics'], LAW:[x+' Department' for x in ['Civil Law','Remedial Law','Tax Law','Mercantile Law','Criminal Law','Political Law','Labor Law']], SOLL:[]}
BS='Bachelor of Science'; AB='Bachelor of Arts'; MS='Master of Science'; MA='Master of Arts'; PHD='Doctor of Philosophy'
DEGREES={}
def add(college,kind,items):
    DEGREES.setdefault(college,{}).setdefault(kind,{}).update(dict(items))
add(GCOE,BS,[('Electronics Engineering','BS-ECE'),('Computer Engineering','BS-CpE'),('Chemical Engineering','BS-ChE'),('Civil Engineering','BS-CE'),('Industrial Engineering','BS-IE'),('Industrial Engineering with specialization in Data Analytics','BS-IE'),('Industrial Engineering with specialization in Information Technology','BS-IE'),('Industrial Engineering with specialization in Service Management','BS-IE'),('Manufacturing and Robotics Engineering with specialization in Industrial Robotics Systems','BS-MRE'),('Manufacturing and Robotics Engineering with specialization in Human Robot Interaction','BS-MRE'),('Mechanical Engineering with specialization in Mechatronics Engineering','BS-ME')])
add(GCOE,MS,[(x,'MS-'+a) for x,a in [('Chemical Engineering','ChE'),('Civil Engineering','CE'),('Electronics and Communications Engineering','ECE'),('Industrial Engineering','IE'),('Mechanical Engineering','ME'),('Manufacturing Engineering','ManE')]])
add(CCS,BS,[('Computer Science major in Software Technology','BS-CS-ST'),('Computer Science major in Network and Information Security','BS-CS-NIS'),('Computer Science major in Computer Systems Engineering','BS-CS-CSE'),('Information Systems','BS-IS'),('Information Technology','BS-IT'),('Information Security','BS-ISec')]); add(CCS,MS,[('Computer Science','MS-CS'),('Data Science','MS-DS')])
add(CLA,AB,[(x,'AB-'+a) for x,a in [('Behavioral Sciences, major in Organizational and Social Systems Development','BHS'),('Development Studies','DVS'),('History','HIS'),('Southeast Asian Studies','SEA'),('International Studies, major in American Studies','IS-AMS'),('International Studies, major in European Studies','IS-EUS'),('International Studies, major in Japanese Studies','IS-JPS'),('International Studies, major in Chinese Studies','IS-CNS'),('Literature major in Creative Writing','LIT-CW'),('Literature major in Literary and Cultural Studies','LIT-LC'),('Philippine Studies, major in Filipino in Mass Media','PHS'),('Political Science','PLS'),('Communication Arts','CA'),('Organizational Communication','OC'),('Philosophy','PHL'),('Psychology','PSY'),('Sociology','SOC')]]); add(CLA,BS,[('Psychology','BS-PSY')])
add(COS,BS,[(x,'BS-'+a) for x,a in [('Biochemistry','BCHEM'),('Biology major in Medical Biology','BIO'),('Biology major in Molecular Biology and Biotechnology','BIO'),('Biology major in Systematics and Ecology','BIO'),('Chemistry','CHEM'),('Chemistry major in Food Science','CHEM'),('Chemistry minor in Business Studies','CHEM'),('Human Biology','HUMBIO'),('Mathematics with specialization in Business Applications','MATH'),('Mathematics with specialization in Computer Applications','MATH'),('Statistics major in Actuarial Science','STAT'),('Physics minor in Economics','PHY'),('Physics minor in Finance','PHY'),('Physics with specialization in Materials Science','PHY'),('Physics with specialization in Medical Instrumentation','PHY'),('Premed Physics','PHY'),('Animal Biology','ABIO')]])
add(COB,BS,[(x,'BS-'+a) for x,a in [('Accountancy','A'),('Advertising Management','ADV'),('Applied Corporate Management','APC'),('Business Management','MGT'),('Entrepreneurship','ENT'),('Interdisciplinary Business Studies','IBS'),('Legal Management','LGL'),('Management of Financial Institutions','FIN'),('Marketing Management','MKT'),('Management Accounting with Business Analytics','MA'),('Management Accounting','MA')]]); DEGREES[COB][BS]['Accountancy']='BSA'; add(COB,PHD,[('Business','PhD-Business')])
add(CED,'Bachelor of Early Childhood Education',[('Early Childhood Education','BECED')]); add(CED,'Bachelor of Secondary Education',[(x,'BSEd') for x in ['English','Science with specialization in Biology','Science with specialization in Chemistry','Science with specialization in Physics']]); add(CED,PHD,[('Education, major in Educational Leadership and Management','PhD-ELM')])
add(SOE,BS,[('Applied Economics major in Financial Economics','BS-AEF'),('Applied Economics major in Industrial Economics','BS-AEI')]); add(SOE,AB,[('Economics','AB-ECON')]); add(SOE,MS,[('Economics','MS-ECON')]); add(LAW,AB,[('Legal Studies and Sustainable Development','AB-LSSD')]); add(LAW,'Juris Doctor',[('Law','JD')])
# Custom graduate/specialized programs can be typed directly; no guessed official code.
# Graduate programs documented in the respective college program listings.
add(GCOE,PHD,[('Electronics and Communications Engineering','PhD-ECE'),('Industrial Engineering','PhD-IE'),('Manufacturing Engineering','PhD-MFGE')]); add(GCOE,'Master of Engineering',[('Electronics and Communications Engineering','MEng-ECE')])
add(CCS,PHD,[('Computer Science','PhD-CS')]); add(CCS,MS,[('Information Technology','MS-IT')]); add(CCS,'Doctor in Information Technology',[('Information Technology','DIT')]); add(CCS,'Master in Information Technology',[('Information Technology','MIT')]); add(CCS,'Master in Information Security',[('Information Security','MINFSEC')])
add(CLA,MA,[(x,'MA-'+a) for x,a in [('Behavioral Science, track in Organization and Social Systems Development','BHS'),('Behavioral Science, track in Environmental Studies','BHS'),('Communication','COMM'),('Development Policy','DEV'),('International Studies major in Asian Studies','IS'),('International Studies major in European Studies','IS'),('Political Science','PS'),('Philosophy','PHL'),('Literary, Cultural and Performance Studies','LCPS')]])
add(CLA,PHD,[(x,'PhD-'+a) for x,a in [('Philippine Studies – Language, Culture and Media','PHST'),('Psychology','PSY'),('Sociology','SOC'),('History','HIS'),('Philosophy','PHL'),('Literature','LIT')]])
add(CLA,'Master of Fine Arts',[('Creative Writing','MFA-CW')]); add(CLA,'Master of Arts in Education',[('Religious and Values Education','MAED-RVE')])
add(COS,MS,[('Biology','MS-BIO'),('Physics','MS-PHY')]); add(COS,PHD,[('Chemistry','PhD-CHEM'),('Mathematics','PhD-MATH'),('Physics','PhD-PHY')])
add(COB,MS,[(x,'MS-'+a) for x,a in [('Computational Finance','CF'),('Accountancy','A'),('Entrepreneurship','ENT'),('Marketing','MKT'),('Financial Engineering','FE'),('Industrial Relations Management','IRM')]])
add(COB,'Master of Business Administration',[('Business Administration','MBA')]); add(COB,'Doctor of Business Administration',[('Business Administration','DBA')]); add(COB,'Master in Risk and Insurance Management',[('Risk and Insurance Management','MRIM')]); add(COB,'Master of Marketing Communications',[('Marketing Communications','MMC')]); add(SOE,PHD,[('Economics','PhD-ECON')])
add(CED,'Master in Teaching',[('English in Basic Education','MT-English'),('Mathematics in Basic Education','MT-Math')])
# Only the five degree types declared in the original document.tex.
LADDER = 'Bachelor and Master of Science'
MEP = 'Master of Engineering Program'
DEGREE_TYPES = [BS, LADDER, MEP, MS, PHD]
# The original template explicitly supplies these ECE abbreviations.
add(GCOE, LADDER, [('Electronics Engineering', 'BS-MS-ECE')])
add(GCOE, MEP, [('Electronics and Communications Engineering', 'MEP-ECE')])
# Do not offer programs belonging to degree types outside the template.
DEGREES = {college: {kind: programs for kind, programs in group.items()
                     if kind in DEGREE_TYPES} for college, group in DEGREES.items()}

