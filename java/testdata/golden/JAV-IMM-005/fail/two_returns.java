// java-kind: library

package com.example;

import java.util.List;

public class TwoReturns {
    private final List<String> primary;
    private final List<String> secondary;

    public TwoReturns(List<String> primary, List<String> secondary) {
        this.primary = primary;
        this.secondary = secondary;
    }

    public List<String> pick(boolean first) {
        if (first) {
            return primary;
        }
        return secondary;
    }
}
