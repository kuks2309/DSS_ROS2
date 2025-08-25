# turtle_controller/setup.py
from setuptools import setup
import os
from glob import glob

package_name = 'turtle_controller'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # Launch 파일 포함
        (os.path.join('share', package_name, 'launch'), 
         glob(os.path.join('launch', '*launch.[pxy][yma]*'))),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Your Name',
    maintainer_email='your_email@example.com',
    description='TurtleSim 제어를 위한 ROS2 패키지',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            # Python 노드 등록 - _py 접미사 사용
            'move_straight_py = turtle_controller.move_straight:main',
            'move_circle_py = turtle_controller.move_circle:main',
            'move_square_py = turtle_controller.move_square:main',
        ],
    },
)