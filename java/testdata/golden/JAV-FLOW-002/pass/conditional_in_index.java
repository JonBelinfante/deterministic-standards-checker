// java-kind: library

package com.example;

public class ConditionalInIndex {
    int pick(boolean ready, boolean late, int[] values) {
        return ready ? values[late ? 1 : 0] : 0;
    }
}
