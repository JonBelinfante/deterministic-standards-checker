// java-kind: library

package com.example;

public class TableOfRows {
    void fill(Code[] codes) {
        codes[17] = new Code(0xfffffee, 28);
    }

    record Code(int bits, int length) {
    }
}
