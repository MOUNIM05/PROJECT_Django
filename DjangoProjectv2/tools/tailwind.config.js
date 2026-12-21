module.exports = {
    content: ['./{accounts,stat_app,linear_algebra}/templates/**/*.html', './stat_app/static/stat_app/import.js'],
    theme: {
        extend: {
            colors: ({ colors }) => ({ brand: colors.indigo }),
            boxShadow: { xs: '0 1px 2px rgb(15 23 42 / 0.04)' },
        },
    },
};
