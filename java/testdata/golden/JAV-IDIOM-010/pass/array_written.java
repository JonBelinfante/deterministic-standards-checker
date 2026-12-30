// java-kind: library

package com.example;

public class ArrayWritten {
    void clear(int[] values) {
        for (int index = 0; index < values.length; index++) {
            values[index] = 0;
        }
    }
}
