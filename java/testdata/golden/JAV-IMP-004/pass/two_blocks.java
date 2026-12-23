// java-kind: library

package com.example;

import java.util.List;
import java.util.Map;

import static java.lang.Math.max;
import static java.lang.Math.min;

public class TwoBlocks {
    private List<String> names;
    private Map<String, String> pairs;

    int computeSpread(int first, int second) {
        return max(first, second) - min(first, second);
    }
}
