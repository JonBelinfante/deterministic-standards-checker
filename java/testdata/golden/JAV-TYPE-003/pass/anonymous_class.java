// java-kind: library

package com.example;

import java.util.Comparator;

public class AnonymousClass {
    private final Comparator<String> order = new Comparator<String>() {
        @Override
        public int compare(String left, String right) {
            return 0;
        }
    };
}
