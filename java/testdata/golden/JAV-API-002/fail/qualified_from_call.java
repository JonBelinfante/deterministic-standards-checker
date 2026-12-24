// java-kind: library

package com.example;

public class QualifiedFromCall {
    public void run(Object x) {
        java.util.Date.from(x);
    }
}
