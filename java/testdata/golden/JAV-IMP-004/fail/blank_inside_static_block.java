// java-kind: library

package com.example;

import java.util.List;

import static java.lang.Math.max;

import static java.lang.Math.min;

public class BlankInsideStaticBlock {
    private List<String> names;

    int computeSpread(int first, int second) {
        return max(first, second) - min(first, second);
    }
}
