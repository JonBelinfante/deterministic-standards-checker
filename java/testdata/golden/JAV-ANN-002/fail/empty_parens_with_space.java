// java-kind: library

package com.example;

/** Holder. */
public class EmptyParensWithSpace {
    /** First. */
    @Override( )
    public String toString() {
        return "x";
    }

    /** Second. */
    @Override ()
    public int hashCode() {
        return 1;
    }

    /** Third. */
    @Override(/* none */)
    public boolean equals(Object other) {
        return false;
    }
}
