"""
Unit tests for ROS2 workspace initialization.
Tests verify that all required directories, packages, and files exist.
"""
import os
import pytest
from pathlib import Path


class TestWorkspaceStructure:
    """Test that workspace directory structure is correct."""
    
    @pytest.fixture
    def workspace_root(self):
        """Get the workspace root directory."""
        # Tests run from ur3e_ws/, so parent is project root
        return Path(__file__).parent
    
    def test_workspace_directory_exists(self, workspace_root):
        """Test that ur3e_ws directory exists."""
        ws_dir = workspace_root / "ur3e_ws"
        assert ws_dir.exists(), "ur3e_ws directory should exist"
        assert ws_dir.is_dir(), "ur3e_ws should be a directory"
    
    def test_src_directory_exists(self, workspace_root):
        """Test that ur3e_ws/src directory exists."""
        src_dir = workspace_root / "ur3e_ws" / "src"
        assert src_dir.exists(), "ur3e_ws/src directory should exist"
        assert src_dir.is_dir(), "ur3e_ws/src should be a directory"
    
    def test_non_ros2_directories_exist(self, workspace_root):
        """Test that non-ROS2 directories exist."""
        required_dirs = [
            "maude_specs",
            "experiments/configs",
            "experiments/tasks",
            "experiments/scenarios",
            "experiments/results",
            "experiments/bags",
            "models",
            "docs"
        ]
        
        for dir_path in required_dirs:
            full_path = workspace_root / dir_path
            assert full_path.exists(), f"{dir_path} directory should exist"
            assert full_path.is_dir(), f"{dir_path} should be a directory"


class TestROS2Packages:
    """Test that all ROS2 packages are created correctly."""
    
    @pytest.fixture
    def src_dir(self):
        """Get the src directory."""
        workspace_root = Path(__file__).parent
        return workspace_root / "ur3e_ws" / "src"
    
    @pytest.mark.parametrize("package_name", [
        "ur3e_msgs",
        "ur3e_sim",
        "ur3e_ai",
        "ur3e_maude",
        "ur3e_control",
        "ur3e_experiment",
        "ur3e_dashboard",
        "ur3e_bringup"
    ])
    def test_package_exists(self, src_dir, package_name):
        """Test that each package directory exists."""
        package_dir = src_dir / package_name
        assert package_dir.exists(), f"{package_name} package should exist"
        assert package_dir.is_dir(), f"{package_name} should be a directory"
    
    @pytest.mark.parametrize("package_name", [
        "ur3e_msgs",
        "ur3e_sim",
        "ur3e_ai",
        "ur3e_maude",
        "ur3e_control",
        "ur3e_experiment",
        "ur3e_dashboard",
        "ur3e_bringup"
    ])
    def test_package_xml_exists(self, src_dir, package_name):
        """Test that each package has package.xml."""
        package_xml = src_dir / package_name / "package.xml"
        assert package_xml.exists(), f"{package_name}/package.xml should exist"
        assert package_xml.is_file(), f"{package_name}/package.xml should be a file"


class TestAmentCMakePackage:
    """Test ur3e_msgs package structure (ament_cmake)."""
    
    @pytest.fixture
    def ur3e_msgs_dir(self):
        """Get the ur3e_msgs directory."""
        workspace_root = Path(__file__).parent
        return workspace_root / "ur3e_ws" / "src" / "ur3e_msgs"
    
    def test_cmakelists_exists(self, ur3e_msgs_dir):
        """Test that CMakeLists.txt exists."""
        cmake_file = ur3e_msgs_dir / "CMakeLists.txt"
        assert cmake_file.exists(), "ur3e_msgs/CMakeLists.txt should exist"
        assert cmake_file.is_file(), "CMakeLists.txt should be a file"
    
    def test_msg_directory_exists(self, ur3e_msgs_dir):
        """Test that msg/ directory exists."""
        msg_dir = ur3e_msgs_dir / "msg"
        assert msg_dir.exists(), "ur3e_msgs/msg directory should exist"
        assert msg_dir.is_dir(), "msg should be a directory"
    
    def test_srv_directory_exists(self, ur3e_msgs_dir):
        """Test that srv/ directory exists."""
        srv_dir = ur3e_msgs_dir / "srv"
        assert srv_dir.exists(), "ur3e_msgs/srv directory should exist"
        assert srv_dir.is_dir(), "srv should be a directory"
    
    def test_package_xml_has_rosidl_dependencies(self, ur3e_msgs_dir):
        """Test that package.xml has rosidl dependencies."""
        package_xml = ur3e_msgs_dir / "package.xml"
        content = package_xml.read_text()
        assert "rosidl_default_generators" in content, "package.xml should have rosidl_default_generators"
        assert "rosidl_default_runtime" in content, "package.xml should have rosidl_default_runtime"


class TestAmentPythonPackages:
    """Test Python package structures (ament_python)."""
    
    @pytest.fixture
    def src_dir(self):
        """Get the src directory."""
        workspace_root = Path(__file__).parent
        return workspace_root / "ur3e_ws" / "src"
    
    @pytest.mark.parametrize("package_name", [
        "ur3e_sim",
        "ur3e_ai",
        "ur3e_maude",
        "ur3e_control",
        "ur3e_experiment",
        "ur3e_dashboard",
        "ur3e_bringup"
    ])
    def test_setup_py_exists(self, src_dir, package_name):
        """Test that setup.py exists."""
        setup_py = src_dir / package_name / "setup.py"
        assert setup_py.exists(), f"{package_name}/setup.py should exist"
        assert setup_py.is_file(), f"setup.py should be a file"
    
    @pytest.mark.parametrize("package_name", [
        "ur3e_sim",
        "ur3e_ai",
        "ur3e_maude",
        "ur3e_control",
        "ur3e_experiment",
        "ur3e_dashboard",
        "ur3e_bringup"
    ])
    def test_setup_cfg_exists(self, src_dir, package_name):
        """Test that setup.cfg exists."""
        setup_cfg = src_dir / package_name / "setup.cfg"
        assert setup_cfg.exists(), f"{package_name}/setup.cfg should exist"
        assert setup_cfg.is_file(), f"setup.cfg should be a file"
    
    @pytest.mark.parametrize("package_name", [
        "ur3e_sim",
        "ur3e_ai",
        "ur3e_maude",
        "ur3e_control",
        "ur3e_experiment",
        "ur3e_dashboard",
        "ur3e_bringup"
    ])
    def test_init_py_exists(self, src_dir, package_name):
        """Test that __init__.py exists in package module."""
        init_py = src_dir / package_name / package_name / "__init__.py"
        assert init_py.exists(), f"{package_name}/{package_name}/__init__.py should exist"
        assert init_py.is_file(), f"__init__.py should be a file"
    
    @pytest.mark.parametrize("package_name", [
        "ur3e_sim",
        "ur3e_ai",
        "ur3e_maude",
        "ur3e_control",
        "ur3e_experiment",
        "ur3e_dashboard",
        "ur3e_bringup"
    ])
    def test_test_directory_exists(self, src_dir, package_name):
        """Test that test/ directory exists."""
        test_dir = src_dir / package_name / "test"
        assert test_dir.exists(), f"{package_name}/test directory should exist"
        assert test_dir.is_dir(), f"test should be a directory"
    
    @pytest.mark.parametrize("package_name", [
        "ur3e_sim",
        "ur3e_ai",
        "ur3e_maude",
        "ur3e_control",
        "ur3e_experiment",
        "ur3e_dashboard"
    ])
    def test_config_directory_exists(self, src_dir, package_name):
        """Test that config/ directory exists (except ur3e_msgs and ur3e_bringup)."""
        config_dir = src_dir / package_name / "config"
        assert config_dir.exists(), f"{package_name}/config directory should exist"
        assert config_dir.is_dir(), f"config should be a directory"


class TestBringupPackage:
    """Test ur3e_bringup package specific structure."""
    
    @pytest.fixture
    def bringup_dir(self):
        """Get the ur3e_bringup directory."""
        workspace_root = Path(__file__).parent
        return workspace_root / "ur3e_ws" / "src" / "ur3e_bringup"
    
    def test_launch_directory_exists(self, bringup_dir):
        """Test that launch/ directory exists."""
        launch_dir = bringup_dir / "launch"
        assert launch_dir.exists(), "ur3e_bringup/launch directory should exist"
        assert launch_dir.is_dir(), "launch should be a directory"
    
    def test_config_directory_exists(self, bringup_dir):
        """Test that config/ directory exists."""
        config_dir = bringup_dir / "config"
        assert config_dir.exists(), "ur3e_bringup/config directory should exist"
        assert config_dir.is_dir(), "config should be a directory"


class TestGitignore:
    """Test .gitignore file."""
    
    @pytest.fixture
    def workspace_root(self):
        """Get the workspace root directory."""
        return Path(__file__).parent
    
    def test_gitignore_exists(self, workspace_root):
        """Test that .gitignore file exists."""
        gitignore = workspace_root / ".gitignore"
        assert gitignore.exists(), ".gitignore should exist"
        assert gitignore.is_file(), ".gitignore should be a file"
    
    def test_gitignore_has_build_artifacts(self, workspace_root):
        """Test that .gitignore excludes build artifacts."""
        gitignore = workspace_root / ".gitignore"
        content = gitignore.read_text()
        
        required_ignores = [
            "build/",
            "install/",
            "log/",
            "__pycache__/",
            "*.pt",
            "*.pth",
            "*.onnx",
            ".vscode/",
            ".idea/",
            ".DS_Store",
            "Thumbs.db"
        ]
        
        for ignore_pattern in required_ignores:
            assert ignore_pattern in content, f".gitignore should contain {ignore_pattern}"


class TestReadme:
    """Test README.md file."""
    
    @pytest.fixture
    def workspace_root(self):
        """Get the workspace root directory."""
        return Path(__file__).parent
    
    def test_readme_exists(self, workspace_root):
        """Test that README.md file exists."""
        readme = workspace_root / "README.md"
        assert readme.exists(), "README.md should exist"
        assert readme.is_file(), "README.md should be a file"
    
    def test_readme_has_workspace_structure(self, workspace_root):
        """Test that README.md documents workspace structure."""
        readme = workspace_root / "README.md"
        content = readme.read_text()
        assert "Workspace Structure" in content or "workspace structure" in content.lower()
    
    def test_readme_has_build_instructions(self, workspace_root):
        """Test that README.md has build instructions."""
        readme = workspace_root / "README.md"
        content = readme.read_text()
        assert "colcon build" in content
    
    def test_readme_has_prerequisites(self, workspace_root):
        """Test that README.md lists prerequisites."""
        readme = workspace_root / "README.md"
        content = readme.read_text()
        assert "ROS2" in content or "ros2" in content.lower()
        assert "Python" in content or "python" in content.lower()
