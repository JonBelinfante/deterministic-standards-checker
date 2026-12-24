// java-kind: library

package com.example;

public class TableRowNamed {
    private static final int CODE_LENGTH = 28;

    void fill(Code[] codes) {
        codes[17] = new Code(0xfffffee, CODE_LENGTH);
    }

    record Code(int bits, int length) {
    }
}
