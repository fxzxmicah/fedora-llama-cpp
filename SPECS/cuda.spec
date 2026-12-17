%global cuda_version 13.4.3
%global cuda_series %(echo '%{cuda_version}' | cut -d. -f1,2)

%global debug_package %{nil}

Name:           cuda
Version:        %{cuda_version}
Release:        1%{?dist}
Summary:        NVIDIA CUDA runtime and development libraries
License:        NVIDIA Proprietary
URL:            https://developer.nvidia.com/cuda/toolkit/

Source0:        https://developer.download.nvidia.com/compute/cuda/%{version}/local_installers/cuda_%{version}_linux.run
Source1:        cuda.pc.in
Source2:        cuda-check-toolchain.cu

ExclusiveArch:  x86_64

BuildRequires:  gcc-c++
BuildRequires:  gzip
BuildRequires:  jq
BuildRequires:  tar
BuildRequires:  which

%description
NVIDIA CUDA runtime and development libraries.

%package libs
Summary: CUDA runtime libraries

%description libs
The CUDA runtime libraries required to run applications.

%package devel
Summary: CUDA development tools and libraries
Requires: %{name}-libs = %{version}-%{release}

%description devel
The CUDA development headers, compiler, and static libraries.

%prep
%setup -q -c -T
sh %{SOURCE0} --check
sh %{SOURCE0} --tar xf --no-same-owner \
    ./builds/cuda_documentation/EULA.txt ./builds/version.json \
    ./builds/cccl ./builds/cuda_crt ./builds/cuda_cudart \
    ./builds/cuda_culibos ./builds/cuda_nvcc ./builds/libcublas \
    ./builds/libnvptxcompiler ./builds/libnvvm
jq -e --arg version '%{version}' \
    '.cuda.version | split(".")[:2] == ($version | split(".")[:2])' \
    builds/version.json >/dev/null

%build

%install
install -dm0755 %{buildroot}%{_bindir}
install -dm0755 %{buildroot}%{_includedir}/cuda
install -dm0755 %{buildroot}%{_libdir}/cmake
install -dm0755 %{buildroot}%{_libdir}/pkgconfig
install -dm0755 %{buildroot}%{_libdir}/stubs
install -dm0755 %{buildroot}%{_prefix}/nvvm
install -dm0755 %{buildroot}%{_prefix}/src
install -dm0755 %{buildroot}%{_licensedir}/%{name}-libs
install -dm0755 %{buildroot}%{_licensedir}/%{name}-devel

for component in builds/*; do
    test -d "${component}" || continue
    name=${component##*/}
    for directory in bin include lib64 nvvm src; do
        test -d "${component}/${directory}" || continue
        case "${directory}" in
            bin) destination=%{_bindir} ;;
            include) destination=%{_includedir}/cuda ;;
            lib64) destination=%{_libdir} ;;
            nvvm) destination=%{_prefix}/nvvm ;;
            src) destination=%{_prefix}/src ;;
        esac
        install -dm0755 "%{buildroot}${destination}"
        cp -a "${component}/${directory}/." "%{buildroot}${destination}/"
    done
    if test -f "${component}/LICENSE"; then
        install -pm0644 "${component}/LICENSE" \
            "%{buildroot}%{_licensedir}/%{name}-devel/LICENSE.${name}"
    fi
done

for package in libs devel; do
    install -pm0644 builds/cuda_documentation/EULA.txt \
        "%{buildroot}%{_licensedir}/%{name}-${package}/EULA.txt"
done

for library in cuda cudart cublas; do
    stubdir=
    library_version=%{cuda_series}
    case "${library}" in
        cuda) stubdir=/stubs ;;
        cublas) library_version=$(jq -er '.libcublas.version' builds/version.json) ;;
    esac
    sed \
        -e 's|@libdir@|%{_libdir}|g' \
        -e 's|@includedir@|%{_includedir}/cuda|g' \
        -e "s|@library@|${library}|g" \
        -e "s|@version@|${library_version}|g" \
        -e "s|@stubdir@|${stubdir}|g" \
        %{SOURCE1} > "%{buildroot}%{_libdir}/pkgconfig/${library}-%{cuda_series}.pc"
done

sed -i \
    -e '/^LD_LIBRARY_PATH[[:space:]]*+=/d' \
    -e 's|^INCLUDES[[:space:]]*+=.*|INCLUDES        +=  "-I$(TOP)/include/cuda" $(_SPACE_)|' \
    -e 's|^SYSTEM_INCLUDES[[:space:]]*+=.*|SYSTEM_INCLUDES +=  "-isystem" "$(TOP)/include/cuda/cccl" $(_SPACE_)|' \
    -e 's|^LIBRARIES[[:space:]]*=+.*|LIBRARIES        =+ $(_SPACE_) "-L$(TOP)/%{_lib}" "-L$(TOP)/%{_lib}/stubs"|' \
    %{buildroot}%{_bindir}/nvcc.profile

sed -i \
    -e 's|/include/cccl"|/include/cuda/cccl"|g' \
    -e 's|/include"|/include/cuda"|g' \
    %{buildroot}%{_libdir}/cmake/*/*header-search.cmake

%check
%{buildroot}%{_bindir}/nvcc -arch=sm_86 --cudart=shared \
    %{SOURCE2} -lcublas -lcublasLt -lcuda -o cuda-toolchain-check

%files libs
%license %{_licensedir}/%{name}-libs/*
%{_libdir}/*.so.*

%files devel
%license %{_licensedir}/%{name}-devel/*
%{_bindir}/*
%{_includedir}/cuda
%{_libdir}/*.so
%{_libdir}/*.a
%{_libdir}/cmake/*
%{_libdir}/pkgconfig/*.pc
%{_libdir}/stubs
%{_prefix}/nvvm
%{_prefix}/src/*

%changelog
* Fri Dec 18 2026 Fxzx micah <48860358+fxzxmicah@users.noreply.github.com> - 13.4.3-1
- Package the official CUDA runfile independently of Fedora CUDA repositories.

* Sun Sep 20 2026 Fxzx micah <48860358+fxzxmicah@users.noreply.github.com> - 13.4-1
- Update CUDA to 13.4.

* Thu May 28 2026 Fxzx micah <48860358+fxzxmicah@users.noreply.github.com> - 13.3-1
- Update CUDA to 13.3.

* Tue May 05 2026 Fxzx micah <48860358+fxzxmicah@users.noreply.github.com> - 13.2-1
- Repackage CUDA runtime and development files into standard Fedora paths.
