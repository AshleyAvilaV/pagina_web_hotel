const DASHBOARD_DATA = {
   monthBookings: 130,
   occupancyRate: 86,
   guestsToday: 23,
   newInquiries: 12,
   months: ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"],
   occupancyByMonth: [88, 85, 82, 75, 58, 62, 74, 70, 48, 45, 60, 86],
   roomTypes: ["Estándar", "Deluxe", "Suite", "Familiar"],
   bookingsByRoomType: [38, 32, 18, 12],
   incomeByMonth: [12000, 15000, 18000, 20000, 22000, 25000, 30000, 28000, 26000, 24000, 22000, 20000],
};

const COLORS = {
   verde: "#00493d",
   dorado: "#DA6104",
   verderClaro: "#5D8A46",
   cafe: "#A67A2E",
   rojo: "#b5402f",
   blanco: "#ffffff",
   gris: "#6e6760",
};

const renderStats = () => {
   document.getElementById("monthBookings").textContent = DASHBOARD_DATA.monthBookings;
   document.getElementById("occupancyRate").textContent = DASHBOARD_DATA.occupancyRate;
   document.getElementById("guestsToday").textContent = DASHBOARD_DATA.guestsToday;
   document.getElementById("newInquiries").textContent = DASHBOARD_DATA.newInquiries;
};

const renderOccupancyChart = () => {
   new Chart(document.getElementById("occupancyChart"), {
      type: "bar",
      data: {
         labels: DASHBOARD_DATA.months,
         datasets: [
            {
               label: "Ocupación",
               data: DASHBOARD_DATA.occupancyByMonth,
               backgroundColor: COLORS.verde,
               borderColor: COLORS.verde,
            },
         ],
      },
      options: {
         maintainAspectRatio: false,
         legend: {
            display: false,
         },
         tooltips: {
            callbacks: { label: (tooltipItem) => "Ocupación: " + tooltipItem.yLabel + "%" },
         },
         scales: {
            yAxes: [{ ticks: { beginAtZero: true, max: 100, callback: (value) => value + "%" } }],
            xAxes: [{ gridLines: { display: false } }],
         },
      },
   });
};

const renderIncomePerMonthChart = () => {
   new Chart(document.getElementById("incomePerMonthChart"), {
      type: "line",
      data: {
         labels: DASHBOARD_DATA.months,
         datasets: [
            {
               label: "Ingresos",
               data: DASHBOARD_DATA.incomeByMonth,
               backgroundColor: COLORS.dorado,
               borderColor: COLORS.dorado,
               fill: false,
            },
         ],
      },
      options: {
         maintainAspectRatio: false,
         legend: {
            display: false,
         },
         tooltips: {
            callbacks: { label: (tooltipItem) => "Ingresos: $" + tooltipItem.yLabel },
         },
         scales: {
            yAxes: [{ ticks: { beginAtZero: true, callback: (value) => "$" + value } }],
            xAxes: [{ gridLines: { display: false } }],
         },
      },
   });
};

const renderRoomTypesChart = () => {
   new Chart(document.getElementById("roomTypesChart"), {
      type: "doughnut",
      data: {
         labels: DASHBOARD_DATA.roomTypes,
         datasets: [
            {
               data: DASHBOARD_DATA.bookingsByRoomType,
               backgroundColor: [COLORS.verde, COLORS.dorado, COLORS.verderClaro, COLORS.cafe],
               borderColor: COLORS.blanco,
               borderWidth: 2,
            },
         ],
      },
      options: {
         maintainAspectRatio: false,
         legend: {
            position: "bottom",
         },
         tooltips: {
            callbacks: { label: (tooltipItem, data) => data.labels[tooltipItem.index] + ": " + data.datasets[0].data[tooltipItem.index] + " reservas" },
         },
      },
   });
};

Chart.defaults.global.defaultFontFamily = "Source Sans 3";
Chart.defaults.global.defaultFontColor = COLORS.gris;

renderStats();
renderOccupancyChart();
renderRoomTypesChart();
renderIncomePerMonthChart();
