// java-kind: library

package com.example;

public class PrefixIncrementElement {
    void bump(int[] values) {
        for (int index = 0; index < values.length; index++) {
            ++values[index];
        }
    }
}
