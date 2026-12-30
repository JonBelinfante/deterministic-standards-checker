// java-kind: library

package com.example;

import java.util.List;

public class MethodParametersOnType {
    String[] names(int[] sizes) {
        return new String[sizes[0]];
    }

    String[] labels(@SuppressWarnings("unused") int[] sizes) {
        return new String[2];
    }

    String[] titles(List<int[]> rows) {
        return new String[rows.size()];
    }
}
