// java-kind: library

package com.example;

import java.util.Comparator;

public class IfaceComparator {
    Comparator<String> make() {
        return new Comparator<String>() {
            @Override
            public int compare(String a, String b) {
                return 1;
            }
        };
    }
}
