// java-kind: library

package com.example;

import static sun.misc.Unsafe.ADDRESS_SIZE;

public class StaticImportFromSun {
    int readAddressSize() {
        return ADDRESS_SIZE;
    }
}
