// java-kind: library

package com.example;

import java.util.List;

public class MethodGenericParameter {
    String names(List<int[]> rows)[] {
        return new String[rows.size()];
    }
}
