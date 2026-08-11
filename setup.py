from setuptools import setup, find_packages

with open("requirements.txt") as f:
	install_requires = f.read().strip().split("\n")

# get version from __version__ variable in user_growth_app/__init__.py
from user_growth_app import __version__ as version

setup(
	name="user_growth_app",
	version=version,
	description="用户服务开通/流失数据管理、分析与大屏展示",
	author="Candidate",
	author_email="candidate@example.com",
	packages=find_packages(),
	zip_safe=False,
	include_package_data=True,
	install_requires=install_requires,
)
