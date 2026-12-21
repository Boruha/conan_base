from conan import ConanFile
from conan.tools.cmake import CMakeToolchain, CMake, CMakeDeps, cmake_layout
from conan.tools.files import copy
from os import path

class BaseRecipe:
    # Optional metadata
    license     = "GPL-3.0-or-later"
    author      = "Borja Pozo Wals", "borja.pozo@gmail.com"

    # Binary configuration
    settings = "os", "compiler", "build_type", "arch"
    options  = {
        "shared"         : [True, False],
        "fPIC"           : [True, False],
        "unit_test"      : [True, False],
        "benchmark_test" : [True, False]
    }
    default_options = {
        "shared"         : False, 
        "fPIC"           : True,
        "unit_test"      : False,
        "benchmark_test" : False
    }

    # Libraries provided by the package, set by each recipe (empty = header-only)
    package_libs = ()

    def requirements(self):
        if self.options.get_safe("unit_test"):
            self.requires("gtest/1.18.0")

        if self.options.get_safe("benchmark_test"):
            self.requires("benchmark/1.9.5")

    def config_options(self):
        if self.settings.os == "Windows":
            self.options.rm_safe("fPIC")

    def configure(self):
        if self.options.shared:
            self.options.rm_safe("fPIC")

    def layout(self):
        cmake_layout(self)

    def generate(self):
        compiler_name = self.settings.get_safe("compiler")
        compiler_c    = { "msvc": "cl", "clang": "clang", "gcc": "gcc" }
        compiler_cxx  = { "msvc": "cl", "clang": "clang++", "gcc": "g++" }

        tc = CMakeToolchain(self)
        if compiler_name in compiler_c:
            tc.variables["CMAKE_C_COMPILER"] = compiler_c[compiler_name] 
        if compiler_name in compiler_cxx:
            tc.variables["CMAKE_CXX_COMPILER"] = compiler_cxx[compiler_name]
        tc.variables["UNIT_TEST"]      = self.options.get_safe("unit_test")
        tc.variables["BENCHMARK_TEST"] = self.options.get_safe("benchmark_test")
        tc.generate()

        deps = CMakeDeps(self)
        deps.generate()

    def build(self):
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def package_info(self):
        self.cpp_info.libs = list(self.package_libs)
        self.cpp_info.includedirs = ['include']

        self.cpp_info.set_property("cmake_find_mode", "both")

    def package(self):
        copy(self, "*.hpp", path.join(self.source_folder, "include"), path.join(self.package_folder, "include"))

        copy(self, "conanfile.py", self.source_folder, self.package_folder)
        copy(self, "CMakeLists.txt", self.source_folder, self.package_folder)
        copy(self, "compiler_options.cmake", self.source_folder, self.package_folder)

    
class ConanBase(ConanFile):
    name    = "conan_base"
    version = "1.0.0"
    package_type = "python-require"
    # Optional metadata
    license     = "GPL-3.0-or-later"
    author      = "Borja Pozo Wals", "borja.pozo@gmail.com"