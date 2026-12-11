# Third-party notices

## FMI 3.0.2 XML schemas

The files in `schemas/fmi/3.0.2/` are copied from the official Modelica Association Project FMI repository, tag `v3.0.2`:

https://github.com/modelica/fmi-standard/tree/v3.0.2/schema

Copyright (C) 2008-2011 MODELISAR consortium, 2012-2024 Modelica Association Project "FMI".

The FMI XML schema files are released under the BSD 2-Clause license:

Redistribution and use in source and binary forms, with or without modification, are permitted provided that the following conditions are met:

1. Redistributions of source code must retain the above copyright notice, this list of conditions and the following disclaimer.
2. Redistributions in binary form must reproduce the above copyright notice, this list of conditions and the following disclaimer in the documentation and/or other materials provided with the distribution.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

The FMI specification documentation is separately licensed under CC BY-SA 4.0; this repository vendors the XSD schema source files only.

## Modelica Association Reference FMUs v0.0.42

The FMI integration test downloads the official `Reference-FMUs.zip` release from:

https://github.com/modelica/Reference-FMUs/releases/tag/v0.0.42

Release asset SHA-256:
`b6b4a195b9c0f6bdd3459cd949cbb35fc21ee2049d6dab4cb7a3ba7da63b1e97`

The Reference-FMUs source and examples are released under the BSD 2-Clause license. The CI workflow verifies the complete release asset digest before extracting or executing the BouncingBall reference FMU. The FMU is used only as a public interoperability test fixture; it is not a DingoOS-originated model or experimental result.
