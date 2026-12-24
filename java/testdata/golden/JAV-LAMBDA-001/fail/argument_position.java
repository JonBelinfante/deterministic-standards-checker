// java-kind: library

package com.example;

import java.util.Comparator;
import java.util.List;

public class ArgumentPosition {
    void order(List<String> values) {
        values.sort(new Comparator<String>() {
            @Override
            public int compare(String a, String b) {
                return 1;
            }
        });
    }
}
