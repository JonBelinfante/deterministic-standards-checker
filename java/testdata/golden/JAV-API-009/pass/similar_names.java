// java-kind: library

package com.example;

public class SimilarNames {
    public String run(Helper helper) {
        helper.toLowerCaseRoot();
        helper.toLower();
        helper.tolowercase();
        helper.lowerCase();
        helper.toUpper();
        helper.ToUpperCase();
        return helper.toUpperCases();
    }

    private interface Helper {
        String toLowerCaseRoot();

        String toLower();

        String tolowercase();

        String lowerCase();

        String toUpper();

        String ToUpperCase();

        String toUpperCases();
    }
}
