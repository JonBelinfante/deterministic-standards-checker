// java-kind: library

package com.example;

public class FlagAsConditionalOperand {
    private boolean ready;

    boolean render(boolean compact) {
        boolean result = ready ? compact : false;
        return result;
    }
}
