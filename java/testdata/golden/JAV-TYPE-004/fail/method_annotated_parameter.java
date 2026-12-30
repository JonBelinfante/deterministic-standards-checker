// java-kind: library

package com.example;

public class MethodAnnotatedParameter {
    String names(@SuppressWarnings("unused") int[] sizes)[] {
        return new String[2];
    }
}
