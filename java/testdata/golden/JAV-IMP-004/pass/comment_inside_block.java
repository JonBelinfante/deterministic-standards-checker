// java-kind: library

package com.example;

import java.util.List;
// The map holds the pairs.
import java.util.Map;

import static java.lang.Math.max;
// The smaller of two values.
import static java.lang.Math.min;

public class CommentInsideBlock {
    private List<String> names;
    private Map<String, String> pairs;

    int computeSpread(int first, int second) {
        return max(first, second) - min(first, second);
    }
}
