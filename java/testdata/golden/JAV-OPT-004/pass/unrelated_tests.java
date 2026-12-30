// java-kind: library

package com.example;

public class UnrelatedTests {
    public boolean both(Order first, Order second) {
        return first != null && second != null;
    }

    public boolean otherPath(Order first, Order second) {
        return first != null && second.customer() != null;
    }
}
