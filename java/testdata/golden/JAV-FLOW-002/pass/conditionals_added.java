// java-kind: library

package com.example;

public class ConditionalsAdded {
    int pick(boolean ready, boolean late) {
        return (ready ? 1 : 0) + (late ? 2 : 0);
    }
}
