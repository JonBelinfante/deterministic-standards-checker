// java-kind: library

package com.example;

import static java.lang.Math.max;

import java.util.List;

public class StaticBeforeOrdinary {
    private List<String> names;

    int computeLarger(int first, int second) {
        return max(first, second);
    }
}
