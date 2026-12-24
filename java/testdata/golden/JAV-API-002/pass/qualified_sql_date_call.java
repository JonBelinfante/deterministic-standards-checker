// java-kind: library

package com.example;

public class QualifiedSqlDateCall {
    public void run(String s) {
        java.sql.Date.valueOf(s);
    }
}
