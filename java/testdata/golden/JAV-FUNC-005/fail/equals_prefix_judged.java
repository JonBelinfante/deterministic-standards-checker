// java-kind: library

package com.example;

public class EqualsPrefixJudged {
    private int low;
    private int high;

    public boolean equalsLoosely(Object other) {
        if (other == this) {
            return true;
        }
        if (!(other instanceof EqualsPrefixJudged)) {
            return false;
        }
        EqualsPrefixJudged that = (EqualsPrefixJudged) other;
        if (that.low != low) {
            return false;
        }
        if (that.high != high) {
            return false;
        }
        return true;
    }
}
