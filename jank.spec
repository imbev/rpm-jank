%global toolchain clang

%global jank_commit 15a4be957ebe655fd2ef1b9cc1c8221798c94fdd
%global bdwgc_commit 327ef1f8c80a611b2f8b915850c8b2fd38e6595e
%global cpptrace_commit 33a8348af776eb91c091390c0eb8a099cd1525b7
%global cppinterop_commit 28b0830da72dfc52728bb58ba0b55d802d95c7eb
%global isocline_commit 8d6dc1ef95b1b46711e66eb23d39d4467a0fcdac
%global folly_commit e54ca53d2d57dc8dd205873f93b5a2715b0fee5e
%global zip_commit 52d1c1d00831c4f10ef8a6bb12ae6bb3e57743b9
%global immer_commit 282629d01917d4c7d0aba2322de700c6d1111276
%global stduuid_commit 3afe7193facd5d674de709fccc44d5055e144d7a
%global json_commit 02dfbea39d94b8d19ddcd0eabfdc943a65bf3368

Name:           jank
Version:        0.1
Release:        3%{?dist}
Summary:        jank is the native Clojure dialect with seamless C++ interop.
License:        MPL-2.0

Source0:        https://github.com/jank-lang/jank/archive/%{jank_commit}.tar.gz
Source1:        https://github.com/jank-lang/bdwgc/archive/%{bdwgc_commit}.tar.gz
Source2:        https://github.com/jank-lang/cpptrace/archive/%{cpptrace_commit}.tar.gz
Source3:        https://github.com/jank-lang/cppinterop/archive/%{cppinterop_commit}.tar.gz
Source4:        https://github.com/daanx/isocline/archive/%{isocline_commit}.tar.gz
Source5:        https://github.com/jank-lang/folly/archive/%{folly_commit}.tar.gz
Source6:        https://github.com/jank-lang/zip/archive/%{zip_commit}.tar.gz
Source7:        https://github.com/jank-lang/immer/archive/%{immer_commit}.tar.gz
Source8:        https://github.com/jank-lang/stduuid/archive/%{stduuid_commit}.tar.gz
Source9:        https://github.com/jank-lang/json/archive/%{json_commit}.tar.gz

BuildRequires:  %{toolchain}
BuildRequires:  cmake
BuildRequires:  git

BuildRequires:  boost-devel
BuildRequires:  clang-devel
BuildRequires:  libdwarf-devel
BuildRequires:  libzstd-devel
BuildRequires:  llvm-devel
BuildRequires:  zlib-devel

Requires:       clang
Requires:       boost-devel
Requires:       libdwarf-devel
Requires:       libzstd-devel
Requires:       redhat-rpm-config


%description
%{summary}


%prep

%setup -q -n jank-%{jank_commit}

patch -p1 --fuzz=0 <<'PATCH'
--- a/compiler+runtime/CMakeLists.txt
+++ b/compiler+runtime/CMakeLists.txt
@@ -912,6 +912,8 @@
   LLVM clang-cpp
   isocline
   ZLIB::ZLIB
+  zstd
+  dwarf
 )
 
 if(WIN32)

--- a/compiler+runtime/src/cpp/jank/aot/processor.cpp
+++ b/compiler+runtime/src/cpp/jank/aot/processor.cpp
@@ -329,1 +329,1 @@
-      for(auto const &lib : { "-ljank-static-runtime", "-lm" })
+      for(auto const &lib : { "-ljank-static-runtime", "-lm", "-ldwarf", "-lzstd" })
@@ -345,1 +345,1 @@
-      for(auto const &lib : { "-ljank-dynamic-runtime", "-lLLVM", "-lclang-cpp", "-lm", "-lz" })
+      for(auto const &lib : { "-ljank-dynamic-runtime", "-lLLVM", "-lclang-cpp", "-lm", "-lz", "-ldwarf", "-lzstd" })
PATCH

%define third_party "compiler+runtime/third-party"
mkdir -p %{third_party}/bdwgc
tar -xzf %{SOURCE1} --strip-components=1 -C %{third_party}/bdwgc
tar -xzf %{SOURCE2} --strip-components=1 -C %{third_party}/cpptrace
tar -xzf %{SOURCE3} --strip-components=1 -C %{third_party}/cppinterop
tar -xzf %{SOURCE4} --strip-components=1 -C %{third_party}/isocline
tar -xzf %{SOURCE5} --strip-components=1 -C %{third_party}/folly
tar -xzf %{SOURCE6} --strip-components=1 -C %{third_party}/zip
tar -xzf %{SOURCE7} --strip-components=1 -C %{third_party}/immer
tar -xzf %{SOURCE8} --strip-components=1 -C %{third_party}/stduuid
tar -xzf %{SOURCE9} --strip-components=1 -C %{third_party}/json
mkdir %{third_party}/boost-multiprecision/include && \
    echo "add_library(Boost::multiprecision INTERFACE IMPORTED GLOBAL)" \
    > %{third_party}/boost-multiprecision/CMakeLists.txt

cd "compiler+runtime"
%set_build_flags
./bin/configure \
    -GNinja \
    -DCMAKE_INSTALL_PREFIX=%{_prefix} \
    -Dllvm_dir=/usr/lib64/llvm23/lib64 \
    -Dclang_dir=/usr/lib64/llvm23/lib64 \
    -DCPPTRACE_USE_EXTERNAL_LIBDWARF=ON \
    -DCPPTRACE_FIND_LIBDWARF_WITH_PKGCONFIG=ON \
    -DCMAKE_POLICY_VERSION_MINIMUM=3.5

%end


%build
cd "compiler+runtime"
./bin/compile


%install
cd "compiler+runtime"
DESTDIR=%{buildroot} ./bin/install


%files
%{_bindir}/jank
%{_prefix}/lib/jank/0.1
%{_datadir}/.clang-format
%{_datadir}/gdb


%changelog
#

