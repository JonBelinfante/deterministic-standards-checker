// java-kind: library

package com.example;

import java.util.List;

public class NoParametersReturnsValue {
    int total() {
        return 0;
    }

    List<String> names() {
        return List.of();
    }

    int[] sizes() {
        return new int[0];
    }
}
