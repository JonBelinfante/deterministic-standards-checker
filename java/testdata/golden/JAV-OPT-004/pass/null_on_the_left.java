// java-kind: library

package com.example;

public class NullOnTheLeft {
    public boolean both(Order order) {
        return null != order && null != order.customer();
    }

    public boolean mixed(Order order) {
        return null != order && order.customer() != null;
    }
}
