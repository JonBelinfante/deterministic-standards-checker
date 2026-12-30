// java-kind: library

package com.example;

import java.util.List;

public class ListUsedOtherwise {
    int sum(List<Integer> values) {
        int total = 0;
        for (int index = 0; index < values.size(); index++) {
            total += values.get(index) + values.size();
        }
        return total;
    }
}
