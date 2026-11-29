

export function addTrack(){
    let trackContainer = document.querySelector('.tractlist-container');
    let trackTemplate = document.querySelector('#track-template');
    
    const trackInputs = trackTemplate.content.cloneNode(true);
    trackContainer.appendChild(trackInputs);

    
}

export function addStreamingLink() {
    let linkContainer = document.querySelector(".link-container");
    let linkTemplate = document.querySelector("#streaming-template");

    const linkInputs = linkTemplate.content.cloneNode(true);
    linkContainer.appendChild(linkInputs);
}

export function removeTemplate(){
    let removeRowBtns = document.querySelectorAll(".remove-row");
    removeRowBtns.forEach(btn => {
        btn.addEventListener('click', (e) => {
            const row = e.target.closest(".template");
            if (row) {
                row.remove();
            }
        });
    });
}

