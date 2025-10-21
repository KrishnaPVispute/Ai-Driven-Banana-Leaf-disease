# from setuptools import setup,find_packages
# from typing import List

# hypen_e_dot ='-e .'
# def get_requirements(file_path:str)->List[str]:
#     requirements =[]
#     with open(file_path) as file_obj:
#         requirements = file_obj.readlines()
#         requirements = [req.replace('\n',"")for req in requirements]
#         if hypen_e_dot in requirements:
#             requirements.remove(hypen_e_dot)
#         return requirements

# setup(
#         name= "Ai Driven Crop Diseaase Prediction",
#         version='0.0.1',
#         author="Krishnavispute",
#         author_email='Krishnavispute2004@gmail.com',
#         install_requires=get_requirements("requirements.txt"),
#         packages=find_packages()
#     )

