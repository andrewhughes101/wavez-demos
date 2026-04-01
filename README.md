# WAVEZ


### Command refs


TSO commands

```sh
tsocmd "lu"
```

or

```sh
echo "lu" | mvscmdauth --pgm=IKJEFT1B --systsin=stdin --systsprt=*
```


CICS start

```sh
jsub hughes.regions.iyk2zpz1.dfhstart
```
or if it's in a unix file
```sh
jsub -f dfhstart.jcl
```

CICS Stop

```sh
opercmd "MODIFY IYK2ZPZ1,CEMT PERFORM SHUTDOWN"
```

Check if a data set is in use

```sh
opercmd -v -w "d grs,res=(*,'DATASET_NAME') scope=*"
```


Update a CICS CSD

```sh
echo "DEFINE PROGRAM(MYPROG) GROUP(MYGRP)" | mvscmd --pgm=DFHCSDUP --steplib=CTS630.CICS760.SDFHLOAD --DFHCSD=HUGHEA.REGIONS.IYK2ZPZ1.DFHCSD --sysprint=* --sysin=stdin
```

### Links

Grub -> https://github.com/andrewhughes101/grub