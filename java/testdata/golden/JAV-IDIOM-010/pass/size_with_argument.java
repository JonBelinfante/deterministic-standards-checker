// java-kind: library

package com.example;

import java.util.List;

public class SizeWithArgument {
    int sum(List<Integer> values) {
        int total = 0;
        for (int index = 0; index < values.size(1); index++) {
            total += values.get(index);
        }
        return total;
    }
}
