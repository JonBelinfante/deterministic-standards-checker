// java-kind: library

package com.example;

public class ArrayPassedToCall {
    void report(int[] values, int[] other) {
        for (int index = 0; index < values.length; index++) {
            emit(values, other[index]);
        }
    }
}
