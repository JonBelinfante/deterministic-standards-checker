// java-kind: library

package com.example;

public class MethodArrayParameter {
    String names(int[] sizes)[] {
        return new String[sizes[0]];
    }
}
