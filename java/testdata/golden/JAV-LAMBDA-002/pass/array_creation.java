// java-kind: library

package com.example;

import java.util.function.IntFunction;

public class ArrayCreation {
    IntFunction<int[]> maker() {
        return n -> new int[n];
    }
}
