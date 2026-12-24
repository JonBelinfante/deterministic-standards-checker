// java-kind: library

package com.example;

import java.util.List;

public class MethodTypeArgumentsBound {
    int sum(List<Integer> values) {
        int total = 0;
        for (int index = 0; index < values.<String>size(); index++) {
            total += values.get(index);
        }
        return total;
    }
}
