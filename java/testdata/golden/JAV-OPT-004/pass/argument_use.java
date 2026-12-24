// java-kind: library

package com.example;

public class ArgumentUse {
    public boolean ready(Order order) {
        return order != null && find(order) != null;
    }
}
