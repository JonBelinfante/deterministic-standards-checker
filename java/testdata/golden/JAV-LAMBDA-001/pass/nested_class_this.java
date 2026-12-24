// java-kind: library

package com.example;

public class NestedClassThis {
    Runnable make() {
        return new Runnable() {
            @Override
            public void run() {
                Object o = new Object() {
                    @Override
                    public String toString() {
                        return this.getClass().getName();
                    }
                };
            }
        };
    }
}
