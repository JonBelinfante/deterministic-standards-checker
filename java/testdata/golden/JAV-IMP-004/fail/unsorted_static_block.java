// java-kind: library

package com.example;

import java.util.List;

import static java.lang.Math.min;
import static java.lang.Math.max;

public class UnsortedStaticBlock {
    private List<String> names;

    int computeSpread(int first, int second) {
        return max(first, second) - min(first, second);
    }
}
