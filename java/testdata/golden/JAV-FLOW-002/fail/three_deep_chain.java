// java-kind: library

package com.example;

public class ThreeDeepChain {
    int pick(boolean ready, boolean late, boolean early) {
        return ready ? 1 : late ? 2 : early ? 3 : 0;
    }
}
