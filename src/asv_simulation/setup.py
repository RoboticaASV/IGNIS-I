from setuptools import find_packages, setup

package_name = 'asv_simulation'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='root',
    maintainer_email='root@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
	'fake_gps_bridge = asv_simulation.fake_gps_bridge:main',
	'fake_sensors_bridge = asv_simulation.fake_sensors_bridge:main',
	'asv_visualizer = asv_simulation.asv_visualizer:main',
        ],
    },
)
