// java-kind: library

package com.example;

public class SimilarNames {
    public void run(Target target) {
        target.setAccessibility(true);
        target.setAccess(true);
        target.trySetAccess();
        target.isAccessible();
        target.setAccessibleName("name");
    }
}
