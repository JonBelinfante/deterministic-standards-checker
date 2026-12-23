// java-kind: library

package com.example;

import static java.lang.Math.max;
import static java.lang.Math.min;

public class StaticBlockOnly {
    int computeSpread(int first, int second) {
        return max(first, second) - min(first, second);
    }
}
