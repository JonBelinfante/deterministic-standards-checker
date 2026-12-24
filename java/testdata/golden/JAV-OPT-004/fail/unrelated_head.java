// java-kind: library

package com.example;

public class UnrelatedHead {
    public boolean ready(Order first, Order second) {
        return first != null && second != null && second.customer() != null;
    }
}
