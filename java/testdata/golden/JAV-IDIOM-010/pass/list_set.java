// java-kind: library

package com.example;

import java.util.List;

public class ListSet {
    void clear(List<Integer> values) {
        for (int index = 0; index < values.size(); index++) {
            values.set(index, 0);
        }
    }
}
