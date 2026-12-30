// java-kind: library

package com.example;

public class NestedInsideCallArgument {
    int pick(boolean ready, boolean late) {
        return count(ready ? 1 : late ? 2 : 0);
    }

    int count(int n) {
        return n;
    }
}
