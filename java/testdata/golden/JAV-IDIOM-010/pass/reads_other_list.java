// java-kind: library

package com.example;

import java.util.List;

public class ReadsOtherList {
    int sum(List<Integer> values, List<Integer> weights) {
        int total = 0;
        for (int index = 0; index < values.size(); index++) {
            total += weights.get(index);
        }
        return total;
    }
}
